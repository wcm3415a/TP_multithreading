#include <Eigen/Dense>
#include <chrono>
#include <cpr/cpr.h>
#include <iostream>
#include <nlohmann/json.hpp>
#include <string>
#include <thread>

class Task {
public:
  int identifier;
  int size;
  Eigen::MatrixXd a;
  Eigen::VectorXd b;
  Eigen::VectorXd x;
  double time;

  explicit Task(int size, int identifier = 0)
      : identifier(identifier), size(size),
        a(Eigen::MatrixXd::Random(size, size)),
        b(Eigen::VectorXd::Random(size)), x(Eigen::VectorXd::Zero(size)),
        time(0.0) {}

  explicit Task(const nlohmann::json &data)
      : identifier(data.at("identifier").get<int>()),
        size(data.at("size").get<int>()), a(size, size), b(size),
        x(Eigen::VectorXd::Zero(size)),
        time(data.at("time").is_null() ? 0.0 : data.at("time").get<double>()) {
    for (int i = 0; i < size; ++i) {
      b(i) = data.at("b").at(i).get<double>();
      for (int j = 0; j < size; ++j) {
        a(i, j) = data.at("a").at(i).at(j).get<double>();
      }
    }
    if (data.contains("x") && !data.at("x").is_null()) {
      for (int i = 0; i < size; ++i) {
        x(i) = data.at("x").at(i).get<double>();
      }
    }
  }

  explicit Task(const std::string &text) : Task(nlohmann::json::parse(text)) {}

  void work() {
    auto start = std::chrono::steady_clock::now();
    x = a.lu().solve(b);
    auto end = std::chrono::steady_clock::now();
    time = std::chrono::duration<double>(end - start).count();
  }

  nlohmann::json to_json() const {
    nlohmann::json a_json = nlohmann::json::array();
    for (int i = 0; i < size; ++i) {
      nlohmann::json row = nlohmann::json::array();
      for (int j = 0; j < size; ++j) {
        row.push_back(a(i, j));
      }
      a_json.push_back(row);
    }

    nlohmann::json b_json = nlohmann::json::array();
    nlohmann::json x_json = nlohmann::json::array();
    for (int i = 0; i < size; ++i) {
      b_json.push_back(b(i));
      x_json.push_back(x(i));
    }

    return {
        {"identifier", identifier},
        {"size", size},
        {"a", a_json},
        {"b", b_json},
        {"x", x_json},
        {"time", time},
    };
  }
};

int main() {
  const std::string url = "http://127.0.0.1:8000";

  while (true) {
    std::cout << "[Minion C++] En attente d'une tache..." << std::endl;
    cpr::Response r = cpr::Get(cpr::Url{url});

    if (r.status_code != 200) {
      std::cerr << "[Minion C++] Erreur HTTP GET (" << r.status_code
                << "): " << r.error.message << std::endl;
      std::this_thread::sleep_for(std::chrono::seconds(1));
      continue;
    }

    Task task(r.text);
    std::cout << "[Minion C++] Traitement de la tache " << task.identifier
              << " (size=" << task.size << ")..." << std::endl;
    task.work();
    std::cout << "[Minion C++] Tache " << task.identifier << " terminee ("
              << task.time << "s), envoi du resultat" << std::endl;

    cpr::Response post_r =
        cpr::Post(cpr::Url{url}, cpr::Body{task.to_json().dump()},
                  cpr::Header{{"Content-Type", "application/json"}});
    if (post_r.status_code != 200) {
      std::cerr << "[Minion C++] Erreur HTTP POST (" << post_r.status_code
                << "): " << post_r.error.message << std::endl;
    }
  }

  return 0;
}
